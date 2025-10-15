from flask_wtf import FlaskForm
from wtforms.fields import SubmitField, StringField, PasswordField, BooleanField
from wtforms.validators import InputRequired, DataRequired, Length, Regexp,Email


class CheckoutForm(FlaskForm):
    """Form for user checkout."""
    #Personal Info
    username = StringField("Name", validators = [DataRequired(message="Please enter your full name"),
            Length(min=3, max=50)])
    phonenumber = StringField("Mobile number", validators = [DataRequired(message="Please enter your phone number")])
            #Regexp(r"^\+?\d{8,15}$", message="Invalid phone number format")])
    email = StringField("Email", validators = [DataRequired(message="Please enter your email"),
            Email(message="Invalid email format")])

    #Credit Card Info
    accountname = StringField("Account name", validators = [DataRequired()])
    cardnumber = StringField("Card number", validators = [DataRequired(message="Invalid card number"),Length(min=16,max=16)])
    expiry = StringField("Expiry", validators = [DataRequired(), Regexp(r"^(0[1-9]|1[0-2])\/?([0-9]{2})$", message="Invalid expiry date")])
    cvc = StringField("CVC", validators = [DataRequired(), Length(min=3,max=3, message="Invalid CVC")])
    agreeterm = BooleanField("Agree terms and License" , validators = [DataRequired(message="You must agree before proceeding")])
    submit = SubmitField("Complete payment")